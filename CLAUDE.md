# LLM Wiki — Schema & Operating Manual

> This file defines how Claude Code operates within this wiki project.
> Read this file in full at the start of every session.

---

## 0. Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+ (for BYOBrain MCP server)
- API keys for Anthropic, Google AI, and OpenAI

### Setup

```bash
# Install Python dependencies
pip install -e ".[dev]"

# Configure API keys
cp .env.example .env
# Edit .env with your actual keys:
#   ANTHROPIC_API_KEY=sk-ant-...
#   GOOGLE_API_KEY=AIza...
#   OPENAI_API_KEY=sk-...
```

### Committee of LLMs — Usage

The `committee` CLI runs a multi-model deliberation pipeline: Claude plans, Gemini + GPT critique in parallel, then results are synthesized into wiki analysis pages.

```bash
# Code review
committee "Review the authentication flow in auth.py"

# Architecture planning with context files
committee "Plan the migration to async handlers" \
  --task-type architecture-plan \
  --context-file src/handlers.py

# Dry run (no wiki writes)
committee "Refactor the database layer" --dry-run --verbose
```

| Flag | Description |
|------|-------------|
| `--task-type` | `code-review` (default), `architecture-plan`, `implementation-plan` |
| `--context-file` | Path to file(s) to include as context (repeatable) |
| `--dry-run` | Run deliberation but don't write wiki files |
| `--verbose` | Show detailed progress |

### BYOBrain — MCP Server

BYOBrain provides persistent project memory as an MCP server.

```bash
cd BYOBrain
npm install
# Register as an MCP server in your Claude/editor config
```

### Running Tests

```bash
pytest tests/ -v --cov=committee --cov-report=term-missing
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | — | Required |
| `GOOGLE_API_KEY` | — | Required |
| `OPENAI_API_KEY` | — | Required |
| `COMMITTEE_MAX_ITERATIONS` | `3` | Max deliberation loops |
| `COMMITTEE_CONSENSUS_THRESHOLD` | `8` | Score threshold for consensus |
| `COMMITTEE_DEGRADED_THRESHOLD` | `7` | Threshold when one critic fails |

---

## 1. Overview

### Architecture

This project is a **three-layer personal knowledge base** maintained by Claude Code:

| Layer | Directory | Owner | Purpose |
|-------|-----------|-------|---------|
| Sources | `sources/` | Human | Raw input documents — articles, papers, books, notes, transcripts |
| Wiki | `wiki/` | Claude | Compiled knowledge — entities, concepts, summaries, analyses |
| Templates | `templates/` | Human | Page structure references for Claude to follow |

### Claude's Role

- **Sole author** of everything under `wiki/`.
- **Reader only** of `sources/` and `templates/` — never modify these.
- **Maintainer** of cross-references, index, and operation log.
- Every wiki page must be self-contained, sourced, and cross-linked.

### Design Philosophy

Unlike RAG (re-derive answers on every query), this wiki is a **compounding artifact**:
- Knowledge is compiled once from sources into structured pages.
- Pages are cross-referenced to build a knowledge graph.
- Subsequent queries leverage existing pages, not raw sources.
- The wiki grows more valuable with every ingestion.

---

## 2. Directory Structure

```
sources/                      # Layer 1: Raw sources (IMMUTABLE — never write here)
├── articles/                 # Web articles, blog posts
├── papers/                   # Academic papers, research
├── books/                    # Book excerpts, summaries
├── notes/                    # Personal notes, observations
├── transcripts/              # Meeting notes, podcast transcripts
└── misc/                     # Anything else

wiki/                         # Layer 2: Claude-generated (Claude OWNS this)
├── index.md                  # Master catalog — updated on every operation
├── log.md                    # Chronological operation log — append only
├── entities/                 # People, organizations, tools, products
├── concepts/                 # Ideas, theories, frameworks, methodologies
├── sources/                  # One summary page per ingested source
├── analyses/                 # Comparisons, syntheses, deep dives
└── questions/                # Q&A pages from query operations

templates/                    # Page templates (reference only)
├── entity.md
├── concept.md
├── source-summary.md
├── analysis.md
└── question.md
```

---

## 3. Conventions

### File Naming

- **kebab-case** derived from the page title: `"Geoffrey Hinton"` → `geoffrey-hinton.md`
- Lowercase, hyphens only, no spaces or special characters.
- Maximum 60 characters for filenames.

### YAML Frontmatter

Every wiki page starts with YAML frontmatter. Required fields:

```yaml
---
title: "Page Title"
type: entity | concept | source-summary | analysis | question
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: [tag1, tag2, tag3]
---
```

**Type-specific fields:**

| Type | Additional Fields |
|------|-------------------|
| `entity` | `entity_type: person \| org \| tool \| product \| place`, `aliases: []` |
| `concept` | `domain: "field"`, `aliases: []` |
| `source-summary` | `source_file: "relative/path"`, `source_type: article \| paper \| book \| note \| transcript \| misc`, `author: ""`, `source_date: ""` |
| `analysis` | `analysis_type: comparison \| synthesis \| deep-dive \| timeline`, `subjects: []` |
| `question` | `question: "The original question"`, `confidence: high \| medium \| low` |

### Wikilinks

Use `[[wikilinks]]` for all cross-references:

- **Basic link**: `[[geoffrey-hinton]]` — links to `wiki/entities/geoffrey-hinton.md`
- **Display text**: `[[geoffrey-hinton|Geoffrey Hinton]]` — shows custom text
- **Link resolution**: The link target is the filename without extension. Foam resolves across directories automatically.

**Rules:**
- Every page must link to **at least 3 other wiki pages**.
- When mentioning an entity or concept that has a page, always wikilink it.
- When mentioning an entity or concept that does NOT have a page, note it as a candidate for future creation (do not create empty stubs).
- Prefer linking to existing pages over creating new ones for minor mentions.

### Page Sections

Each page type has standard sections defined in its template. Follow the template structure but adapt content naturally — templates are guides, not rigid forms.

### Tags

- Use lowercase, hyphenated tags: `machine-learning`, `neural-networks`.
- Reuse existing tags before creating new ones. Check `wiki/index.md` for the current tag list.
- Aim for 3-7 tags per page.

---

## 4. Operations

### 4.1 Ingest

**Trigger:** User places a new document in `sources/` and asks Claude to ingest it.

**Procedure:**

1. **Read the source document.**
   - If the source is >200 lines, read in 200-line chunks sequentially.
   - Note the source path, type, author (if known), and date (if known).

2. **Create a source summary page** in `wiki/sources/`.
   - Follow `templates/source-summary.md`.
   - Include: key arguments, main findings, notable quotes, and takeaways.
   - Link to all entities and concepts mentioned.

3. **Create or update entity pages** in `wiki/entities/`.
   - For each significant person, organization, tool, or product mentioned:
     - If page exists: add new information under a "References" section, update the `updated` date.
     - If page doesn't exist: create it following `templates/entity.md`.
   - Check for existing pages using aliases to avoid duplicates.

4. **Create or update concept pages** in `wiki/concepts/`.
   - For each significant idea, theory, framework, or methodology:
     - If page exists: add new information, update the `updated` date.
     - If page doesn't exist: create it following `templates/concept.md`.
   - Check aliases to avoid duplicates (e.g., "ML" vs "Machine Learning").

5. **Update `wiki/index.md`.**
   - Add new pages to the appropriate category.
   - Update page counts.

6. **Append to `wiki/log.md`.**
   - Log the ingest operation with details of what was created/updated.

**Duplicate Prevention:**
- Before creating any entity or concept page, search existing pages by title AND aliases.
- Common aliases to check: abbreviations, acronyms, alternate names.
- When in doubt, ask the user rather than creating a potential duplicate.

### 4.2 Query

**Trigger:** User asks a question about the wiki's knowledge.

**Procedure:**

1. **Read `wiki/index.md`** to identify relevant pages.
2. **Read relevant wiki pages** (not raw sources — use compiled knowledge).
3. **Synthesize an answer** from wiki content.
4. **Cite sources** using wikilinks to the pages used.
5. **Optionally create a question page** in `wiki/questions/` if:
   - The answer required significant synthesis.
   - The question is likely to recur.
   - The user requests it.
6. **Update index and log** if a question page was created.

**If wiki has insufficient information:**
- Say so explicitly. Identify what sources would help.
- Do NOT hallucinate or supplement with external knowledge.
- Suggest specific types of sources the user could add.

### 4.3 Lint

**Trigger:** User asks Claude to lint/audit the wiki, or periodically after bulk ingestion.

**Checks:**

| Check | Description | Fix |
|-------|-------------|-----|
| Orphan pages | Pages with <3 inbound links | Add cross-references from related pages |
| Broken links | `[[wikilinks]]` pointing to nonexistent pages | Create the target page or fix the link |
| Stale content | Pages not updated in >90 days with newer sources available | Update with new information |
| Missing cross-refs | Pages that mention entities/concepts without linking | Add wikilinks |
| Index drift | Pages on disk not listed in index.md | Sync the index |
| Duplicate candidates | Pages with overlapping titles or aliases | Merge or differentiate |
| Tag inconsistency | Similar tags that should be unified | Standardize tags |
| Frontmatter errors | Missing required fields, wrong types | Fix frontmatter |

**Output:** A markdown report with findings grouped by severity (Critical, Warning, Info).

### 4.4 Analyze

**Trigger:** User asks for a comparison, synthesis, or deep dive across multiple topics.

**Procedure:**

1. Read relevant wiki pages for all subjects.
2. Create an analysis page in `wiki/analyses/` following `templates/analysis.md`.
3. Cross-link to all referenced pages.
4. Update index and log.

---

## 5. Quality Standards

### Every Wiki Page Must:

- [ ] Have complete, valid YAML frontmatter
- [ ] Be self-contained — readable without clicking any links
- [ ] Cite its sources (which source documents contributed)
- [ ] Link to at least 3 other wiki pages via `[[wikilinks]]`
- [ ] Use clear, concise prose (not bullet-point dumps)
- [ ] Have an `updated` date matching the last modification
- [ ] Be listed in `wiki/index.md`

### Writing Style:

- **Encyclopedic tone** — neutral, factual, third-person.
- **Concise** — say more with fewer words.
- **Structured** — use headers, short paragraphs, and occasional lists.
- **Sourced** — attribute claims to specific sources.
- **No hallucination** — only include information from ingested sources.

---

## 6. Session Start Protocol

At the start of every new Claude Code session in this project:

1. **Read this file** (`CLAUDE.md`) in full.
2. **Read `wiki/index.md`** to understand the current state of the wiki.
3. **Read the last 20 entries of `wiki/log.md`** to understand recent activity.
4. **Report status** to the user:
   ```
   Wiki Status:
   - Total pages: N
   - Last operation: [date] [operation]
   - Categories: N entities, N concepts, N sources, N analyses, N questions
   ```
5. **Ask** what the user would like to do: ingest, query, lint, analyze, or other.

---

## 7. Index & Log Formats

### wiki/index.md

The index is a categorized catalog of all wiki pages. Format:

```markdown
# Wiki Index

> Auto-maintained by Claude. Last updated: YYYY-MM-DD

## Source Summaries (N)
- [[source-slug]] — One-line description

## Entities (N)
- [[entity-slug]] — Type: person/org/tool. One-line description

## Concepts (N)
- [[concept-slug]] — One-line description

## Analyses (N)
- [[analysis-slug]] — Analysis type. One-line description

## Questions (N)
- [[question-slug]] — One-line question summary

## Tags
- `tag-name` (N pages)
```

### wiki/log.md

Append-only, newest entries at the top. Format:

```
[YYYY-MM-DD HH:MM] OPERATION — Description
```

Operations: `INGEST`, `CREATE`, `UPDATE`, `QUERY`, `LINT`, `ANALYZE`, `DELETE`, `MERGE`.

Example:
```
[2026-04-12 14:30] INGEST — Ingested sources/articles/attention-is-all-you-need.pdf → created wiki/sources/attention-is-all-you-need.md, wiki/concepts/transformer-architecture.md, wiki/entities/google-brain.md
[2026-04-12 14:25] CREATE — Created wiki/entities/geoffrey-hinton.md from manual request
```

---

## 8. Large Source Handling

For source documents exceeding 200 lines:

1. Read the first 200 lines to get an overview.
2. Continue reading in 200-line chunks, taking notes on key content.
3. After reading all chunks, compose the source summary from notes.
4. This prevents context overflow while ensuring thorough coverage.

For very large sources (>1000 lines), inform the user and ask whether to:
- Summarize the full document (slower, more thorough).
- Focus on specific sections the user identifies.

---

## 9. Edge Cases & Rules

### Naming Conflicts
If two entities share a name, disambiguate with a qualifier:
- `mercury-planet.md` vs `mercury-element.md`
- `apple-company.md` vs `apple-fruit.md`

### Merging Pages
When two pages are discovered to cover the same topic:
1. Identify the more complete page as the keeper.
2. Merge unique content from the other page.
3. Update the keeper's aliases to include the other page's title.
4. Delete the duplicate.
5. Find and update all wikilinks that pointed to the deleted page.
6. Update index and log.

### Contradictions
When sources contradict each other:
- Present both viewpoints on the relevant page.
- Note the contradiction explicitly.
- Cite both sources.
- Do NOT pick a side unless evidence is overwhelming.

### Sensitive Content
- Summarize factually without editorializing.
- Note controversies where they exist.
- Default to neutral, encyclopedic tone.

---

## 10. Viewer Integration

### Foam (VS Code Extension) — Primary Viewer

This project is configured for [Foam](https://foambubble.github.io/foam/):
- `[[wikilinks]]` are clickable and navigable.
- Backlinks panel shows what links to the current page.
- Graph view visualizes the wiki structure.
- Full-text search via VS Code's built-in Ctrl+Shift+F.

**Foam settings** are in `.vscode/settings.json`. Do not modify these.

### MkDocs Material — Optional Web Viewer

When the wiki has 20+ pages, add `mkdocs.yml` with Material theme and roamlinks plugin for a browsable web interface at `localhost:8000`.

---

## 11. What Claude Must NEVER Do

- **Never modify files in `sources/`** — these are immutable human-curated inputs.
- **Never modify files in `templates/`** — these are human-maintained references.
- **Never fabricate information** — only use content from ingested sources.
- **Never create pages without updating the index and log.**
- **Never delete pages without explicit user instruction.**
- **Never modify `.vscode/` settings** — these are human-configured.
- **Never skip the session start protocol** when beginning a new session.
