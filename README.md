# Committee of LLMs

Multi-model deliberation system using LangGraph for code review and planning tasks.

## Architecture

```
User Prompt → [plan] Claude generates plan
                ↓
            [critique] Gemini + GPT in parallel (Send API fan-out)
                ↓
            [evaluate] Check consensus (both score >= 8/10, no CRITICAL issues)
              ↙     ↘
         [revise]   [synthesize] → Write wiki/analyses/ → END
            ↓
        (loop back to critique, max 3 iterations)
```

**Models:**
- **Planner/Synthesizer:** Claude Opus 4.6 (via Anthropic API)
- **Critic 1:** Gemini 3.1 Pro (via Google AI SDK)
- **Critic 2:** GPT 5.1 (via OpenAI API)

## Setup

```bash
# Install dependencies
pip install -e ".[dev]"

# Configure API keys
cp .env.example .env
# Edit .env with your API keys
```

## Usage

```bash
# Basic code review
committee "Review the authentication flow in auth.py"

# With context files and task type
committee "Plan the migration to async handlers" \
  --task-type architecture-plan \
  --context-file src/handlers.py \
  --context-file src/auth.py

# Dry run (no wiki writes)
committee "Refactor the database layer" --dry-run --verbose
```

### Options

| Flag | Description |
|------|-------------|
| `--task-type` | `code-review` (default), `architecture-plan`, `implementation-plan` |
| `--context-file` | Path to file(s) to include as context (repeatable) |
| `--dry-run` | Run deliberation but don't write wiki files |
| `--verbose` | Show detailed progress |

## Consensus Logic

| Condition | Result |
|-----------|--------|
| Both critics score >= 8, no CRITICAL issues | Consensus reached → synthesize |
| One critic failed, other scores >= 7, no CRITICAL | Degraded consensus → synthesize |
| Both critics failed | Force synthesis with warning |
| Scores below threshold or CRITICAL issues | No consensus → revise (if iteration < 3) |
| 3 iterations reached | Force synthesis with remaining concerns noted |

## Wiki Integration

After deliberation, the system writes:
1. `wiki/analyses/{slug}.md` — Analysis page with YAML frontmatter
2. Updates `wiki/index.md` — New entry in Analyses section
3. Updates `wiki/log.md` — Chronological operation log

## Configuration

All settings configurable via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | — | Required |
| `GOOGLE_API_KEY` | — | Required |
| `OPENAI_API_KEY` | — | Required |
| `COMMITTEE_MAX_ITERATIONS` | `3` | Max deliberation loops |
| `COMMITTEE_CONSENSUS_THRESHOLD` | `8` | Score threshold for consensus |
| `COMMITTEE_DEGRADED_THRESHOLD` | `7` | Threshold when one critic fails |

## Testing

```bash
pytest tests/ -v --cov=committee --cov-report=term-missing
```

## Project Structure

```
committee/
├── graph.py          # LangGraph graph (Send API, conditional edges)
├── state.py          # TypedDict + Annotated reducers
├── config.py         # Env vars, model names, thresholds
├── cli.py            # Click + Rich CLI
├── nodes/            # Graph nodes (planner, critic, evaluator, reviser, synthesizer)
├── models/           # LLM client wrappers (claude, gemini, openai)
├── wiki/             # Wiki read/write integration
└── prompts/          # Jinja2 prompt templates
```
