
# Architecture

## Quick Reference

Oracle is a full-stack poetry analysis application using a layered architecture that separates parsing, domain logic, and presentation layers.

### System Flow
```mermaid
graph TB
    subgraph Backend["Backend API (FastAPI)"]
        1a["1a: GET / — index page"]
        1b["1b: POST /analyze"]
        1c["1c: analyze_poem call"]
        1d["1d: stanza iteration"]
        1e["1e: syllable calculation"]
        1f["1f: GET /health"]
    end

    subgraph Parsing["Domain Parsing"]
        2a["2a: Poem validation"]
        2c["2c: parse_into_stanzas"]
        2d["2d: stanza splitting"]
        2e["2e: title detection"]
        2f["2f: Line creation"]
        2g["2g: Stanza creation"]
    end

    subgraph SyllableLogic["Syllable Counting"]
        3a["3a: get_total_syllables"]
        3c["3c: word iteration"]
        3d["3d: word splitting"]
        3e["3e: Word creation"]
        3f["3f: count_syllables call"]
    end

    subgraph CMUDict["CMU Dictionary & Fallback"]
        4a["4a: dictionary lookup"]
        4b["4b: count_phonetically"]
        4c["4c: phoneme counting"]
        4e["4e: fallback estimation"]
        4f["4f: vowel iteration"]
    end

    subgraph PoeticDevices["Poetic Devices"]
        5a["5a: base.py — anaphora"]
        5b["5b: rhymes.py — rhyme scheme"]
    end

    subgraph Frontend["Frontend (HTMX + Jinja2)"]
        6a["6a: index.html form"]
        6b["6b: hx-post=/analyze"]
        7a["7a: analysis.html fragment"]
        7b["7b: stanza iteration"]
        7c["7c: devices & syllables display"]
    end

    subgraph Integration["Integration & Serving"]
        8a["8a: /static mount"]
        8b["8b: htmx.min.js"]
        8c["8c: Jinja2Templates"]
        8d["8d: autoescaping"]
    end

    subgraph Deployment["Docker Build (single-stage)"]
        10a["10a: python:3.13-slim"]
        10b["10b: pip install requirements"]
        10c["10c: copy oracle/ + static/"]
        10d["10d: uvicorn startup"]
    end

    1a -->|serves page| 6a
    6a -->|submits form| 6b
    6b -->|POST form data| 1b
    1b -->|creates| 2a
    1b -->|calls| 1c
    1c -->|walks stanzas| 1d
    1d -->|collects syllables| 1e
    1c -->|detects devices| 5a
    1c -->|detects devices| 5b
    1b -->|renders| 7a
    7a -->|HTML fragment| 6b
    6b -->|hx-swap into #analysis| 6a

    2a -->|triggers stanzas property| 2c
    2c -->|splits on blanks| 2d
    2d -->|checks first line| 2e
    2e -->|creates Line objects| 2f
    2f -->|wraps in Stanza| 2g

    1e -->|gets syllables from| 3a
    3a -->|accesses words| 3c
    3c -->|splits text| 3d
    3d -->|creates Word objects| 3e
    3e -->|counts syllables| 3f

    3f -->|looks up in CMU| 4a
    4a -->|found: phonetic count| 4b
    4b -->|counts stressed vowel phonemes| 4c
    4a -->|not found: fallback| 4e
    4e -->|counts vowel groups| 4f

    1f -->|verifies CMU dict| 4a

    8a -->|serves| 8b
    8b -->|loaded by| 6a
    8c -->|renders| 1a
    8c -->|renders| 7a
    8d -->|escapes user input in| 8c

    10a -->|installs deps via| 10b
    10b -->|prepares image with| 10c
    10c -->|started by| 10d
    10d -->|runs| 1a

    style Backend fill:#4a9eff,stroke:#1e40af,stroke-width:3px,color:#000
    style Parsing fill:#22c55e,stroke:#15803d,stroke-width:3px,color:#000
    style SyllableLogic fill:#fbbf24,stroke:#b45309,stroke-width:3px,color:#000
    style CMUDict fill:#fb923c,stroke:#c2410c,stroke-width:3px,color:#000
    style PoeticDevices fill:#ef4444,stroke:#991b1b,stroke-width:3px,color:#fff
    style Frontend fill:#ec4899,stroke:#be185d,stroke-width:3px,color:#fff
    style Integration fill:#06b6d4,stroke:#0e7490,stroke-width:3px,color:#000
    style Deployment fill:#a855f7,stroke:#7e22ce,stroke-width:3px,color:#fff
```

### Component Overview

**Backend (Python/FastAPI)**
- `api.py` - endpoints, template rendering, static file serving
- `analyzer.py` - analysis orchestration (baseline metrics + poetic devices)
- `poem_model.py` - Poem domain model with cached properties
- `parser.py` - text parsing into structured objects
- `domain_objects.py` - Word, Line, Stanza models
- `syllable_counter.py` - CMU dictionary lookup + fallback logic
- `main.py` - CLI entry point
- `analysis/*.py` - poetic device modules (anaphora in `base.py`, rhymes in `rhymes.py`)
- `intern/lookout.py` - performance monitoring decorator

**Frontend (server-rendered, no build step)**
- `oracle/templates/index.html` - main page: poem form, HTMX wiring, inline CSS
- `oracle/templates/analysis.html` - HTML fragment for results and errors, swapped into the page by HTMX
- `static/htmx.min.js` - HTMX library, served by FastAPI at `/static`
- Jinja2 templates with autoescaping; no React, no bundler, no node_modules

**Infrastructure**
- Single-stage Docker build (`python:3.12-slim`)
- One FastAPI process serves the page, the analysis fragments, and static assets
- Render deployment; port from the `PORT` env var (default 8000)

### Key Data Flows

**CLI Flow:**
```
poems/*.txt, *.md
  → read_multiple_poem_files_and_write_analyses()
  → write_poem_analysis()
  → Poem(text, filepath)
  → parse_into_stanzas() → list[Stanza]
  → analyze_poem() → AnalysisResult
  → write *_analysis.txt
```

**Web Flow:**
```
index.html form (HTMX hx-post="/analyze")
  → POST /analyze (form data: poem_text, title)
  → Poem object creation → analyze_poem()
  → analysis.html fragment (or error fragment, HTTP 200)
  → HTMX swaps fragment into #analysis
```

**Deployment:**
```
Docker (single stage):
  python:3.12-slim → pip install requirements.txt
  → copy oracle/ (includes templates) + static/
  → uvicorn oracle.api:app
  → Render
```

### Core Design Principles

- **Domain-driven structure** - Poem/Stanza/Line/Word objects over string manipulation
- **Thin API layer** - FastAPI endpoints are wrappers, no business logic
- **Single deployment** - one Python process serves page, fragments, and static files
- **Separation of concerns** - Parsing, analysis, and presentation are independent modules

---

## Detailed Design History

### 1. Purpose of This Document

This document describes the current architecture of **Oracle** — a Python tool for syllable counting and metrical analysis of English poetry using the CMU Pronouncing Dictionary.

It serves three main purposes:

- to record **why** certain design decisions were made (especially important in a solo/learning project where memory fades quickly)
- to make future refactoring or feature additions easier by providing context
- to serve as a self-reflection and portfolio artifact showing architectural thinking

Last updated: November 2026 (React → HTMX migration)

### 2. Initial Design and Constraints

**Starting point (late 2025):**
- Very simple goal: read .txt poem files → count syllables per line → write basic analysis
- No prior experience writing maintainable medium-sized Python projects
- Strong preference for planning on paper first, then coding
- Constraints:
  - Use only standard library + Poetry + pytest + NLTK (CMUdict)
  - ~~Keep it CLI-based, no web/UI~~ → Extended to web (FastAPI + server-rendered HTMX frontend) while preserving CLI capability
  - Maximize learning: try dataclasses, cached properties, TDD-ish approach, good test coverage

## 3. Evolution of the Architecture

### 3.1 From String-Based Processing to Domain Objects

**Before November 24('Implementation of Poem dataclass' commit):**
- Everything done with strings and functions operating on strings
- Simple but inflexible:
  - No clear structure for poems, stanzas, lines, words
  - Hard to extend for new features (e.g., rhyme detection, variant syllable counts)
  - Code duplication and tangled logic
- Adding any new feature would require extra work and risk of breaking existing code

**Trigger for change:**
- Realized that future features (rhyme schemes, stress patterns, multiple pronunciation handling) need to reason about words/lines/stanzas as **objects**, not substrings
- Wanted to separate "what is a poem structurally" from "how do I analyze it"

**Change:**
- Introduced domain model: `Poem → list[Stanza] → list[Line] → list[Word]`
- Used `@dataclass` + `@cached_property` for clean, efficient access

**Outcome:**
- Much easier to reason about individual parts
- Tests became more focused and readable
- Adding new analysis dimensions became possible without breaking existing code

### 3.2 Separation of Parsing, Analysis, and Output

**After (current):**
- `parser.py` — only responsible for turning raw text into `Poem` object (title skipping, blank-line stanza detection)
- `analyzer.py` — takes `Poem`, walks domain objects, computes metrics (baseline + poetic devices)
- `main.py` + `write_poem_analysis` — I/O and formatting
- `syllable_counter.py` — isolated phonetic + fallback logic

**Outcome:**
- Each module has single responsibility
- Easier to test in isolation
- Clearer mental model when adding features

### 3.3 Expansion to Web Architecture (FastAPI + React)

**Before January 2026:**
- CLI-only tool — sufficient for personal use but limited shareability
- No way for others to try the tool without Python/NLTK setup

**Trigger for change:**
- Wanted to learn FastAPI and a modern JS frontend as practical portfolio skills
- Realized a web interface would make the tool accessible to non-technical users
- Curious about what backend design decisions matter when building for a frontend consumer

**Change (since superseded — see 3.4):**
- Added FastAPI layer (`api.py`) exposing analysis as REST endpoints returning JSON
- Built React+Vite frontend with Tailwind for styling
- Backend served built frontend as static files (single deployment)

**Key learnings about backend-frontend interface:**
- API responses need to be structured for frontend consumption (consistent shapes, clear error handling)
- CORS configuration matters immediately in development
- Pydantic models serve double duty: validation + API documentation
- Health endpoint valuable for deployment monitoring
- Good Modular Backend with Separation of Concerns needs very little to no changes to connect with API and frontend

**Outcome:**
- Core domain logic unchanged — API is a thin layer over existing analyzer
- Same analysis code powers CLI and web

### 3.4 Migration from React + Vite to HTMX (2026)

**Before:**
- React 19 + Vite + Tailwind SPA in a separate frontend, built to `/dist` and served by FastAPI
- axios for API calls, CORS middleware for dev, JSON request/response via Pydantic models
- Multi-stage Dockerfile (Node build stage + Python runtime stage)

**Trigger for change:**
- The UI is a simple form → results flow; the JS toolchain (node_modules, build step, bundler config) cost more than it gave
- Wanted to try the hypermedia approach: server-rendered HTML with HTMX swapping fragments, no client-side state management at all

**Change:**
- Replaced the SPA with two Jinja2 templates: `index.html` (full page with form) and `analysis.html` (result/error fragment)
- `POST /analyze` now accepts form data (`poem_text`, `title`) and returns an HTML fragment with HTTP 200 — even for errors, so HTMX swaps the error message into the result area instead of ignoring a 4xx/5xx response
- Deleted the React app; HTMX served locally from `static/htmx.min.js` at `/static`
- Dockerfile collapsed to a single Python stage (no Node)

**Key learnings:**
- For form-and-fragment UIs, returning HTML directly removes an entire serialization/deserialization layer — no DTOs shaped "for the frontend"
- CORS disappears when frontend and API are same-origin
- The tradeoff: responses are no longer consumable as plain JSON, so the API and UI are now coupled

**Outcome:**
- Single-process deployment got simpler: page, fragments, and static assets from one FastAPI app
- Domain and analysis layers untouched — only the API/presentation layers changed

## 4. Current Architectural Overview

### CLI Flow
```
poems/*.txt, *.md
  → read_multiple_poem_files_and_write_analyses(folder, output_folder)
  → write_poem_analysis()
  → Poem(text, filepath)
  → parse_into_stanzas() → list[Stanza]
  → analyze_poem() → AnalysisResult
  → write *_analysis.txt
```

Flags: `--folder` (default "user poems"), `--output-folder`, `--perf` (enables timing output).

### Web Flow
```
Browser
  → GET / → index.html (form + HTMX)
  → POST /analyze (form data)
  → Poem + analyze_poem()
  → analysis.html fragment
  → hx-swap into #analysis
```

### Endpoints
- `GET /` — full page (Jinja2 template)
- `POST /analyze` — HTML fragment with analysis results or an error message
- `GET /health` — JSON health check; verifies the CMU dictionary loaded by counting syllables in "rhythm" (2 = CMU works, 1 = fallback only)

### Deployment
```
Docker single-stage build:
  python:3.12-slim → pip install requirements.txt
  → copy oracle/ (templates included) + static/
  → uvicorn oracle.api:app (PORT env var, default 8000)
  → Render (render.yaml: docker runtime, PORT=10000)
```

Core layers:
- **Domain layer** — `Poem`, `Stanza`, `Line`, `Word` (dataclasses)
- **Analysis layer** — `analyzer.py` orchestration, syllable counting, anaphora, rhyme detection
- **API layer** — FastAPI endpoints, form handling, template responses; intentionally thin
- **Presentation layer** — Jinja2 templates + HTMX (server-rendered, autoescaped)
- **Infrastructure layer** — file I/O (CLI), static file serving (web), Docker packaging, `intern/lookout.py` performance monitoring


## 5. Key Architectural Decisions


### ADR-001: Introducing Domain Objects
- **Context**
  Switching from string-based operations to working with dataclasses

- **Decision**
  Implementing `Poem > Stanza > Line > Word` data structure using `@dataclass` and `@cached_property`

- **Rationale**
  - String operations became insufficient for future expansions (rhyme schemes, stress patterns, multiple pronunciation variants)
  - Wanted to write analysis per stanza/line/word independently
  - dataclasses provide clean syntax, type hints, and are easy to test

- **Consequences**
  - Positive: modularity, better testability, easier to add features (e.g. `get_all_syllable_variants()`)
  - Negative: slightly more code upfront, small performance overhead (acceptable for this scale)
  - Allowed splitting `get_total_syllables()` and `get_all_syllable_variants()` instead of union return types


### ADR-002: Test-Informed Development Instead of Strict TDD
- **Context**
  Wanted high test coverage but found pure TDD (write test → red → implement → green → refactor) too rigid during learning phase

- **Decision**
  Mostly "test after" + "test during" approach:
  - Write core logic first (often on paper → code)
  - Write comprehensive tests immediately after (or in parallel for tricky parts)
  - Use tests to explore edge cases and document behavior

- **Rationale**
  - Learning phase — strict TDD felt like fighting the language
  - Tests written after still catch regressions and force cleaner APIs
  - High coverage (>85–90%) achieved without burning out

- **Consequences**
  - Positive: good coverage, confidence in refactoring (e.g. domain split)
  - Negative: some tests written later are integration-style instead of pure unit
  - Acceptable tradeoff for first medium-sized project


### ADR-003: Splitting Syllable Methods Instead of Union Return Types

- **Context**
  `get_total_syllables(use_all_variants)` returned `int | list[list[int]]` → caused mypy pain and unclear caller code

- **Decision**
  Split into two public methods with `get_syllable_counts()` as shared implementation:
  - `get_total_syllables() → int` (public)
  - `get_all_syllable_variants() → list[list[int]]` (public)
  - `get_syllable_counts(use_all_variants) → list[int] | list[list[int]]` (internal helper)

- **Rationale**
  Callers get clean, single-purpose methods without union types. The complexity of the union return lives in one internal method instead of spreading through the codebase.

- **Consequences**
  Public API is simpler and more type-safe. Internal implementation can change without affecting callers. Slightly more methods, but each has clear intent.


### ADR-004: Adding FastAPI as Web Backend

- **Context**
  Wanted to expose the analyzer as a web service for accessibility and to learn backend web development

- **Decision**
  Use FastAPI. Initially with Pydantic models for JSON request/response validation; after the HTMX migration (ADR-009) the endpoints take form data and return rendered HTML templates instead.

- **Rationale**
  - FastAPI is modern, well-documented, and good for learning
  - Automatic OpenAPI docs (`/docs`) for free
  - Integrates naturally with the existing codebase
  - Async support available if needed later

- **Consequences**
  - Positive: clean API with validation, auto-generated docs, easy deployment
  - Positive: forced clearer thinking about what data the consumer actually needs
  - Negative: additional dependencies (fastapi, uvicorn, pydantic via FastAPI, python-multipart for forms)
  - API layer is intentionally thin — no business logic lives there


### ADR-005: Adding React + Vite Frontend — SUPERSEDED by ADR-009

- **Context**
  Wanted a modern frontend to make the tool accessible and to learn React since learning through course was not enough to retain knowledge

- **Decision (January 2026)**
  React 19 + Vite + Tailwind CSS, served as static files from FastAPI

- **Rationale**
  - React is industry-standard, good investment for learning
  - Vite provides fast dev experience with HMR
  - Tailwind allows rapid styling without CSS complexity
  - Single deployment: FastAPI serves built frontend from `/dist`

- **Consequences**
  - Positive at the time: interactive UI, frontend/backend developed independently, learning value
  - Negative: JavaScript toolchain complexity (node_modules, build step) for a UI that is just a form and a results box
  - **Superseded:** the React app was replaced by server-rendered Jinja2 + HTMX in 2026 (see ADR-009 and section 3.4)


### ADR-006: Docker for Deployment

- **Context**
  Needed to deploy combined frontend + backend to Render hosting

- **Decision**
  Docker for deployment. Initially a multi-stage build (Node stage for the React build + Python stage); after the HTMX migration the Dockerfile is a single Python stage since there is no JS build step.

- **Rationale**
  - Reproducible builds — same environment locally and in production
  - Portable across container platforms (Render, Railway, Fly.io, etc.)
  - Explicit control over dependencies and build steps

- **Consequences**
  - Positive: single deployable artifact containing everything
  - Positive: not locked into any specific hosting platform's build system
  - Negative: need to maintain Dockerfile, slightly more setup than platform defaults
  - Acceptable: Dockerfile is straightforward and well-documented


### ADR-007: Poetic Devices Folder Structure

- **Context**
  Needed to add more poetic devices to the analysis

- **Decision**
  Added anaphora and rhymes detection to the analysis folder, keeping at this point one file per poetic device

- **Rationale**
  - Keeps code organized
  - Easy to collapse into fewer files if needed
  - Each file is self-contained and easy to understand

- **Consequences**
  - Positive: easy to understand and maintain
  - Positive: easy to collapse into fewer files if needed
  - Positive: easy to keep tests organized
  - Negative: more files to manage
  - Acceptable: current structure is simple and easy to understand


### ADR-008: Rhyme Detection and Phonemes

- **Context**
  Needed to add rhyme detection to the analysis

- **Decision**
  - Added phoneme extraction to Word object and used it for rhyme detection
  - Rhyme detection process contained in its own file due to steps needed for it to work
  - Steps:
    1. Extract phonemes from words
    2. Compare phonemes to find rhymes
    3. Match rhymes in stanzas with patterns
    4. Return rhymes

- **Rationale**
  - A word should know what phonemes it contains
  - Rhyme detection has to be reliable for perfect rhymes (not accounting for slant rhymes yet at this point)
  - Rhyme detection needs to be able to match rhymes in stanzas with patterns

- **Consequences**
  - Positive: rhyme detection is reliable and can be used in the analysis
  - Negative: rhyme detection is scoped to perfect rhymes only
  - Negative: rhyme detection is scoped to stanza level


### ADR-009: Replacing React with HTMX Server-Rendered Frontend

- **Context**
  The React+Vite SPA (ADR-005) worked, but the UI is fundamentally a form that posts text and displays formatted results. Maintaining a JS build pipeline, axios layer, and CORS setup for that was disproportionate, and I wanted to see if the two-stage building can be avoided.

- **Decision**
  - Deleted the React app; replaced it with Jinja2 templates rendered by FastAPI
  - `index.html` — full page with the poem form, wired with `hx-post="/analyze"` and `hx-target="#analysis"`
  - `analysis.html` — partial template rendering either the analysis or an error message, returned with HTTP 200 so HTMX always swaps it into the result area
  - HTMX served as a static file (`static/htmx.min.js` mounted at `/static`) — no CDN dependency
  - Dockerfile reduced to a single Python stage

- **Rationale**
  - Server-rendered HTML + fragment swapping matches the actual interaction model exactly
  - No build step, no node_modules, no CORS (same-origin), no separate frontend deployment artifact
  - Error handling stays in the normal flow: the error fragment renders where the user is looking

- **Consequences**
  - Positive: dramatically simpler toolchain and deployment; one language across the stack
  - Positive: Jinja2 autoescaping keeps user-submitted poem text safe by default
  - Negative: `/analyze` now returns HTML, not JSON — the endpoint is coupled to the UI and is not a clean public API
  - Negative: UI interactivity is limited to what HTMX patterns allow (acceptable for this app)



## 6. Testing and Validation Strategy

**Backend (Python):**
- pytest + comprehensive assertions on structure, content, edge cases
- Focus: unit tests for domain objects & syllable counter, integration for parsing & full analysis flow
- 11 test files in `tests/`, goal: >85% coverage on core logic
- No mocking of external libs (NLTK) — accept it as trusted dependency
- `tmp_path` fixture for all file I/O tests

**API:**
- `tests/test_api.py` — pytest + `fastapi.testclient.TestClient` covering the page, the analyze fragment (including the error fragment), and `/health`
- Templates are covered indirectly through API tests (no browser-level tests)
- FastAPI's `/health` endpoint for runtime verification
- Manual testing via `/docs` (Swagger UI) during development

**Frontend:**
- No automated browser tests yet — acceptable for current scope
- Manual browser testing during development



## 7. Tradeoffs and Known Limitations

**Core analysis:**
- English-only (CMUdict) — intentional scope limitation
- No support for multiple pronunciation selection yet (uses first variant)
- No stress pattern detection (planned)
- Performance not optimized (irrelevant for <1000 poems)
- NLTK data download required — documented in README

**Web architecture:**
- Single deployment model (one FastAPI process serves page, fragments, and static files) — simple but limits independent scaling
- No authentication — intentional for public demo tool
- No API versioning — will address when needed
- `/analyze` returns HTML fragments, not JSON — the endpoint is UI-coupled, not a general-purpose API
- Frontend has no dedicated tests — templates are exercised indirectly via API tests

## 8. Future Considerations

**Analysis features:**
- Support multiple pronunciation variants + best-fit meter detection

**Web/infrastructure:**
- Browser-level tests (Playwright) for the HTMX interactions
- Consider API versioning if public usage grows
- Possibly re-expose a JSON variant of `/analyze` if a non-HTMX consumer ever appears
