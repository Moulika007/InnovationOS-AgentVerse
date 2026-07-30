# InnovationOS AgentVerse

A multi-agent innovation intelligence platform that validates, researches, evolves, and audits your project idea through an 8-agent pipeline.

---

## Pipeline

```
ASTRA → Discovery → GapFinder → Evolution → Critic → Strategy → Consensus → ReportForge
```

| # | Agent | Role |
|---|-------|------|
| 1 | **ASTRA** | Converts raw idea into structured project memory |
| 2 | **Discovery** | Searches 12+ sources for real evidence (GitHub, patents, papers, news…) |
| 3 | **GapFinder** | Identifies feature, tech, market, and research gaps |
| 4 | **Evolution** | Evolves the idea into 4 differentiated product versions |
| 5 | **Critic** | Reviews risks, security, cost, and architecture readiness |
| 6 | **Strategy** | Produces CTO-level implementation strategy and roadmap |
| 7 | **Consensus** | Resolves agent disagreements and produces executive decision |
| 8 | **ReportForge** | Generates investor-ready audit report (Markdown/HTML/JSON/PDF outline) |

---

## Project Structure

```
InnovationOS-AgentVerse/
├── Single-Agent/
│   └── innovationos_single_agent.py   ← runs the full pipeline in one script
└── Multi-Agent/
    ├── astra/
    ├── discovery/
    ├── gapfinder/
    ├── evolution/
    ├── critic/
    ├── strategy/
    ├── consensus/
    └── reportforge/
```

---

## Requirements

- Python 3.11+
- Node.js 18+ (for the frontend)

---

## Setup

**1. Clone the repo**

```bash
git clone https://github.com/Moulika007/InnovationOS-AgentVerse.git
cd InnovationOS-AgentVerse
```

**2. Install Python dependencies**

```bash
pip install fastapi "uvicorn[standard]" pydantic langchain-core langchain-openai httpx numpy sentence-transformers faiss-cpu langgraph python-dotenv
```

**3. Configure environment variables**

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```env
# Required for LLM features (leave blank to use deterministic/local mode)
ASTRA_LLM_PROVIDER=deterministic       # or 'openai'
ASTRA_OPENAI_API_KEY=                  # needed only when provider=openai
ASTRA_MODEL_NAME=gpt-4o-mini

OPENAI_API_KEY=                        # used by all agents when provider=openai
GITHUB_TOKEN=                          # optional – raises GitHub rate limit
PATENTSVIEW_API_KEY=                   # optional – enables patent search
DISCOVERY_CONTACT_EMAIL=               # optional – polite pool for OpenAlex/Crossref
```

**4. Start the backend**

```bash
uvicorn app:app --host 0.0.0.0 --port 8020 --reload
```

API is now live at: `http://localhost:8020`
Interactive docs: `http://localhost:8020/docs`

**5. Start the frontend** *(optional)*

```bash
cd frontend
npm install
npm run dev
```

Frontend is now live at: `http://localhost:3000`

---

## Run – Single Agent Mode

Runs the entire 8-agent pipeline with one command:

```bash
cd Single-Agent
python innovationos_single_agent.py
```

Edit the `IDEA` dictionary inside the script with your own project details before running.

Output is saved to `pipeline_result.json`.

---

## Run – Multi-Agent Mode (step by step)

Run each agent individually and chain outputs. Make sure the backend is running first.

```bash
cd Multi-Agent

# Agent 1 – structure your idea
python -c "
import requests, json
idea = {
    'project_title': 'Your Project',
    'problem_statement': 'Describe the problem',
    'features': ['Feature A', 'Feature B'],
    'target_users': ['Users'],
    'goals': ['Goal'],
    'tech_stack_hint': ['FastAPI']
}
r = requests.post('http://localhost:8020/api/agents/astra/run', json=idea)
json.dump(r.json(), open('astra_output.json','w'), indent=2)
print('ASTRA done')
"

# Agent 2 – discover evidence
python -c "
import requests, json
astra = json.load(open('astra_output.json'))
r = requests.post('http://localhost:8020/api/agents/discovery/run', json={'astra_output': astra})
json.dump(r.json(), open('discovery_output.json','w'), indent=2)
print('Discovery done')
"
```

Each agent's output feeds into the next. See each agent's `README.md` inside its folder for full input/output schemas.

---

## API Endpoints

| Method | Endpoint | Agent |
|--------|----------|-------|
| POST | `/api/agents/astra/run` | ASTRA |
| POST | `/api/agents/discovery/run` | Discovery |
| POST | `/api/agents/gapfinder/run` | GapFinder |
| POST | `/api/agents/evolution/run` | Evolution |
| POST | `/api/agents/critic/run` | Critic |
| POST | `/api/agents/strategy/run` | Strategy |
| POST | `/api/agents/consensus/run` | Consensus |
| POST | `/api/agents/reportforge/run` | ReportForge |
| POST | `/api/workflow/run` | Full pipeline (all agents) |

---

## License

MIT
