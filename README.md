# Talent Market Scout Agent

An AI-powered, human-in-the-loop talent market research agent built with **LangGraph**, **LangChain**, **FastAPI**, **PostgreSQL**, and **React**.

The application turns a hiring request into an evidence-backed market brief. It gathers job advertisements through the Adzuna API, analyses demand, compensation and skills, and produces a structured report in JSON and Markdown.

> **Repository:** https://github.com/Jayesh1808git/Talent_Radar_Market_Scout_Agent

---

## Table of contents

- [What it does](#what-it-does)
- [Architecture](#architecture)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Configuration](#configuration)
- [Run locally](#run-locally)
- [Using the application](#using-the-application)
- [API endpoints](#api-endpoints)
- [How the agent works](#how-the-agent-works)
- [Market brief](#market-brief)
- [Known limitations](#known-limitations)
- [Troubleshooting](#troubleshooting)
- [Security](#security)

---

## What it does

A user provides a job role and location, along with optional preferences such as seniority, employment type, work arrangement and compensation currency.

The agent:

1. Checks whether the request is specific enough to search.
2. Pauses for targeted clarification when the role or location is ambiguous.
3. Generates a search plan.
4. Pauses again for user approval or feedback on the search plan.
5. Calls the Adzuna jobs API through a LangChain tool to retrieve real job advertisements.
6. Deduplicates postings and broadens the search when too few results are found, up to a configured retry limit.
7. Analyses postings in batches and merges the results.
8. Calculates market statistics and generates a Pydantic-structured market brief.
9. Displays the report in the web interface in a readable format.

## Architecture

The backend uses an explicit LangGraph `StateGraph`. Its typed state schema carries the hiring request, clarification data, search plan, retrieved postings, analysis results, final brief, run notes and errors.

### Workflow overview

```mermaid
flowchart TD
    A([Start]) --> B[Intake hiring request]
    B --> C{Request clear?}
    C -- No --> D[Clarification interrupt]
    D --> E[Resume with Command]
    E --> F[Plan search]
    C -- Yes --> F
    F --> G[Search plan approval interrupt]
    G --> H{Approved?}
    H -- No --> I[End / await user changes]
    H -- Yes --> J[Fetch jobs using Adzuna tool]
    J --> K{Enough postings?}
    K -- No, retries remain --> L[Broaden search]
    L --> J
    K -- Yes or retry limit reached --> M[Prepare analysis batches]
    M --> N[Parallel batch analysis using Send]
    N --> O[Merge analysis]
    O --> P[Generate Pydantic market brief]
    P --> Q([End])
```

### Human-in-the-loop

The graph uses LangGraph `interrupt()` for two user decisions:

- **Clarification:** asks targeted questions when the role or location is ambiguous. The run is resumed with `Command(resume=...)` using the same thread ID.
- **Search-plan approval:** presents the generated search plan and waits for approval or feedback before fetching job advertisements.

A PostgreSQL checkpointer stores graph checkpoints so interrupted runs can be resumed.

### Search and analysis

- **Job data:** Adzuna Jobs API.
- **Tool calling:** the Adzuna search function is exposed as a LangChain `@tool` and used by the model-directed search agent.
- **Retrieval controls:** pagination, deduplication and a configurable search-broadening limit.
- **Batch analysis:** postings are split into batches and dispatched through LangGraph's `Send` mechanism; partial analysis results are merged.
- **Statistics:** demand and recent-posting counts, employer counts, comparable salary groups and skill frequencies.
- **Output:** Pydantic models define the report structure; the backend also renders a Markdown report.

---

## Technology stack

| Layer | Technologies |
|---|---|
| Agent orchestration | LangGraph `StateGraph`, `interrupt`, `Command`, `Send` |
| Tool integration | LangChain tools and tool calling |
| Backend API | Python, FastAPI, Uvicorn |
| Language model | Groq API via `langchain-groq` |
| Job data | Adzuna Jobs API |
| Persistence | PostgreSQL, `langgraph-checkpoint-postgres`, SQLAlchemy, psycopg |
| Validation | Pydantic, pydantic-settings |
| HTTP client | httpx |
| Frontend | React, Vite, JavaScript |
| UI libraries | lucide-react, Recharts |

---

## Project structure

```text
Talent_Radar_Market_Scout_Agent/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py
│   │   ├── database/
│   │   ├── graph/
│   │   │   ├── analysis_nodes.py
│   │   │   ├── checkpointer.py
│   │   │   ├── edges.py
│   │   │   ├── nodes.py
│   │   │   ├── state.py
│   │   │   └── workflow.py
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── batching.py
│   │   │   ├── brief_generator.py
│   │   │   ├── job_search_agent.py
│   │   │   ├── llm_analyzer.py
│   │   │   ├── markdown_render.py
│   │   │   ├── market_statistics.py
│   │   │   └── skill_normalizer.py
│   │   ├── tools/
│   │   │   └── adzuna.py
│   │   ├── config.py
│   │   └── main.py
│   ├── requirements.txt
│   └── test_llm.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Prerequisites

Install the following:

- Python 3.11 or later (the project was developed with Python 3.13).
- Node.js and npm.
- PostgreSQL 14 or later, running locally or on a reachable hosted instance.
- A Groq API key.
- An Adzuna API application ID and API key.

Create API credentials through:

- Groq: https://console.groq.com/keys
- Adzuna: https://developer.adzuna.com/

The application requires PostgreSQL. It uses both `DATABASE_URL` and `CHECKPOINT_DATABASE_URL`; these may refer to the same database, but both settings must be configured.

## Configuration

### 1. Backend environment

Create `backend/.env`. The backend settings load `.env` from the backend working directory.

```env
# Application
APP_NAME=Talent Market Scout
APP_ENV=development
DEBUG=true
API_HOST=0.0.0.0
API_PORT=8000
FRONTEND_URL=http://localhost:5173

# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

# Adzuna
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=in

# PostgreSQL
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/talent_scout
CHECKPOINT_DATABASE_URL=postgresql://username:password@localhost:5432/talent_scout?sslmode=disable

# Search configuration
DEFAULT_TARGET_POSTINGS=100
MIN_POSTINGS_THRESHOLD=30
MAX_SEARCH_RETRIES=2
ANALYSIS_BATCH_SIZE=50
```

Use the connection-string format supported by your PostgreSQL provider. For hosted databases, include the SSL parameters required by that provider.

`DATABASE_URL` is used by application database components, while `CHECKPOINT_DATABASE_URL` is used by the asynchronous LangGraph PostgreSQL checkpointer.

Do not commit `.env` or API credentials.

### 2. Frontend environment

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Vite exposes variables prefixed with `VITE_` to browser code. Do not put secrets in this file.

---

## Run locally

Run the backend and frontend in separate terminals.

### 1. Clone the repository

```bash
git clone https://github.com/Jayesh1808git/Talent_Radar_Market_Scout_Agent.git
cd Talent_Radar_Market_Scout_Agent
```

### 2. Start PostgreSQL

Create a database named `talent_scout`, or update the connection strings to use your database.

Example using Docker:

```bash
docker run --name talent-scout-db \
  -e POSTGRES_USER=talent_user \
  -e POSTGRES_PASSWORD=change_me \
  -e POSTGRES_DB=talent_scout \
  -p 5435:5432 \
  -d postgres:16
```

For this example container, set:

```env
DATABASE_URL=postgresql+psycopg://talent_user:change_me@localhost:5435/talent_scout
CHECKPOINT_DATABASE_URL=postgresql://talent_user:change_me@localhost:5435/talent_scout?sslmode=disable
```

The example password and port are placeholders. Use your own credentials and keep them private.

### 3. Install and run the backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install dependencies and start FastAPI:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

During application startup, the FastAPI lifespan initializes the PostgreSQL checkpointer and creates the checkpoint tables.

Backend URLs:

- API root: http://localhost:8000/
- Health check: http://localhost:8000/health
- Swagger API documentation: http://localhost:8000/docs

### 4. Install and run the frontend

Open a second terminal:

```bash
cd Talent_Radar_Market_Scout_Agent/frontend
npm install
npm run dev
```

Vite normally serves the frontend at:

http://localhost:5173

If Vite prints a different local URL, open the URL shown in the terminal.

### 5. Build the frontend

From the `frontend` directory:

```bash
npm run build
```

To preview the production build locally:

```bash
npm run preview
```

---

## Using the application

1. Open the frontend in your browser.
2. Select **New Research**.
3. Enter a job role and location.
4. Set seniority, employment type, work arrangement and currency as needed.
5. Submit the hiring request.
6. Answer the clarification questions if the agent pauses.
7. Review the search plan and approve it, or provide feedback.
8. Allow job retrieval and analysis to finish.
9. Review the generated market brief.

Example clear request:

```text
Role: Data Analyst
Location: Bangalore
Seniority: Any
Work arrangement: Any
Currency: INR
```

Example ambiguous request:

```text
Role: Engineer
Location: Texas
```

The ambiguous request should trigger a clarification pause. For example, the user can specify **Software Engineer** and whether the search should cover the whole state or a particular city.

## API endpoints

The backend exposes these main endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | API welcome message |
| `GET` | `/health` | Health check |
| `POST` | `/api/runs` | Start a research run |
| `POST` | `/api/runs/{thread_id}/resume` | Resume an interrupted graph run |

### Start a research run

`POST /api/runs`

Example request:

```json
{
  "role": "Data Analyst",
  "location": "Bangalore",
  "seniority": "any",
  "employment_type": "any",
  "work_mode": "any",
  "currency": "INR",
  "additional_details": ""
}
```

The response contains the thread ID, workflow status, interruption data (when applicable), run notes, errors and—after completion—the structured brief and Markdown report.

### Resume a run

`POST /api/runs/{thread_id}/resume`

The request body wraps the submitted answer in a `response` field:

```json
{
  "response": {
    "role": "Software Engineer",
    "location_scope": "statewide"
  }
}
```

The exact fields depend on the active interruption (clarification or search-plan approval). Use the same `thread_id` to resume the paused run.

---

## How the agent works

### 1. Request intake and clarification

The intake node stores the hiring request in the typed graph state. Conditional routing checks whether the role and location are sufficiently specific.

When clarification is required, the clarification node calls `interrupt()` with the questions and required fields. The API returns the interrupt payload to the frontend. The frontend submits the user's answer to the resume endpoint, which invokes the graph with `Command(resume=...)` and the original thread ID.

### 2. Search planning and approval

The planning node creates a search plan based on the request, including title variants, location, target posting count and search settings. A second interrupt allows the user to approve the plan before retrieval.

### 3. Job retrieval and broadening

The Adzuna search function is a LangChain tool. The search agent uses model-directed tool calling to request advertisements. The retrieval node handles pagination and deduplicates by job ID.

When the number of postings is below the configured threshold, a conditional edge routes to the broadening node. The search plan is expanded and the graph returns to job retrieval. The maximum number of broadening retries is configurable through `MAX_SEARCH_RETRIES`.

### 4. Batched market analysis

The analysis preparation node splits the retrieved postings into batches. LangGraph's `Send` API dispatches batch analysis work, and the merge node combines partial results.

### 5. Brief generation

The backend calculates market statistics and uses Pydantic schemas to structure the market brief. The report includes a summary, evidence-backed insights, recommendations, hiring outlook and run notes. A Markdown renderer produces the human-readable report.

---

## Market brief

The final brief is designed to include:

- **Summary:** concise description of the observed hiring market.
- **Insights:** demand, recent posting activity, employer activity, compensation disclosure and requested skills. Each insight has a confidence tag and evidence count.
- **Recommendations:** suggested job title, salary band when comparable data is available, and skills to emphasize.
- **Hiring outlook:** one of `Favourable`, `Competitive` or `Hard to fill`, with a reason.
- **Run notes:** clarification questions and answers, number of postings analysed and assumptions.

Salary statistics should only be compared within compatible currency and pay-period groups. When there is not enough comparable compensation information, the report should state that the salary band is insufficient rather than combining unlike values.

## Known limitations

- **Adzuna coverage:** results reflect advertisements returned by Adzuna for the configured country and query. They are not a complete census of all vacancies or the entire talent market.
- **Search relevance:** broad title variants can retrieve adjacent or irrelevant roles. Search results and skill extraction should be reviewed for relevance, especially for niche job titles.
- **Salary disclosure:** many advertisements do not disclose salary. Salary values may be sparse, predicted, or inconsistent in currency and pay period; a reliable salary band cannot always be produced.
- **Hiring outlook:** the classification is a directional interpretation of observed advertisements. The application does not independently measure candidate supply, applicant competition, time-to-hire or employer hiring outcomes.
- **LLM variability:** tool selection, extraction and narrative generation can vary between model runs. Structured output and deterministic statistics reduce, but do not eliminate, this variability.
- **External service limits:** Groq and Adzuna availability, API quotas, rate limits and network failures can affect a run.
- **No authentication:** the current application is intended for local/demo use and does not implement user authentication or per-user authorization.
- **Deployment configuration:** local development settings and localhost URLs must be replaced with secure production configuration before public deployment.
- **Long-term preference memory:** PostgreSQL checkpointing preserves interrupted graph execution. It is not the same as a separate cross-run LangGraph Store for persistent user preferences.

## Troubleshooting

### Backend does not start

- Confirm the backend virtual environment is activated.
- Confirm `backend/.env` exists and contains all required settings.
- Verify PostgreSQL is reachable using the configured connection strings.
- Check that port `8000` is not already in use.

### PostgreSQL connection or checkpoint error

- Confirm the PostgreSQL container/service is running.
- Confirm username, password, host, port and database name in both connection strings.
- Check SSL settings for hosted PostgreSQL providers.
- The application initializes the LangGraph checkpoint schema on startup.

### Frontend cannot reach the backend

- Confirm FastAPI is running at `http://localhost:8000`.
- Check `VITE_API_BASE_URL` in `frontend/.env`.
- Restart Vite after changing environment variables.
- Confirm the backend CORS setting allows the frontend origin.

### Adzuna returns no or too few postings

- Check the Adzuna application ID and key.
- Try a more common role title or broader location.
- Review the search plan and the agent's run notes.
- Search broadening can improve recall, but may also reduce relevance.

### A run is interrupted

An interruption is part of the human-in-the-loop workflow. Use the same thread ID and resume endpoint with the appropriate response payload. Do not create a new run when you intend to resume an existing one.

---

## Security

- Keep Groq and Adzuna credentials in environment variables.
- Never commit `.env` files, API keys, database passwords or production secrets.
- Use placeholder values in `.env.example` when sharing configuration.
- Do not expose backend secrets through `VITE_` environment variables.

---

## License

No license has been specified in this repository. Add a `LICENSE` file before redistributing or reusing the project.
