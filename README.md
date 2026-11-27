# Oracle of the Abyss

A full-stack poetry analysis application that counts syllables, identifies structural patterns, and detects basic poetic devices in poems. Features a FastAPI backend with a server-rendered HTMX frontend — no JavaScript build step.

## Overview

Oracle analyzes poems by breaking them into structural components (stanzas, lines, words) and counting syllables using the CMU Pronouncing Dictionary. The tool handles common poetic devices like contractions and elisions, making it suitable for analyzing both classical and contemporary poetry.

Built with modular architecture that separates parsing, analysis, and data modeling for easier refactoring and extension.

## Features

- **Accurate syllable counting** using the CMU Pronouncing Dictionary
- **Elision detection** for contractions like "o'er" and "you're"
- **Automatic title detection** (quoted, all-caps, or filename-matching)
- **Stanza structure analysis** with line and syllable counts per stanza
- **Poetic device detection**: anaphora, rhyme schemes
- **Batch processing** for multiple poem files
- **Fallback estimation** for words not in the CMU dictionary
- **Web interface** for interactive poem analysis (HTMX)
- **Importable Python API** for programmatic use

## Installation

### Prerequisites

- Python 3.13 or higher
- Poetry (for dependency management)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/Cerbers/oracle-of-the-abyss.git
cd oracle-of-the-abyss
```

2. Install Python dependencies:
```bash
poetry install
```

3. Download the CMU Pronouncing Dictionary:
```bash
python -m nltk.downloader cmudict
```

## Usage

### Running as a Server

Start the FastAPI server:

```bash
uvicorn oracle.api:app --reload
```

The app will be available at `http://localhost:8000`. A single process serves everything: the poem form at `/`, the `POST /analyze` fragment endpoint, static assets (HTMX) at `/static`, and the auto-generated API docs at `/docs`.

### CLI Usage

Place your poem files (`.txt` or `.md` format) in the `user poems` folder and run:
```bash
poetry run python -m oracle.main
```

This will generate analysis files for each poem with the suffix `_analysis.txt`.

Empty or whitespace-only files in the source folder are ignored.

Specify a custom folder to read poems from:
```bash
poetry run python -m oracle.main --folder "insert absolute or relative path"
```

Specify a separate output folder for the analysis files:
```bash
poetry run python -m oracle.main --folder "path/to/poems" --output-folder "path/to/output"
```

Enable performance timing output:
```bash
poetry run python -m oracle.main --perf --folder "insert absolute or relative path"
```

### Programmatic Usage

```python
from pathlib import Path
from oracle.poem_model import Poem
from oracle.analyzer import analyze_poem

# Load a poem
poem_text = """Born out of the void
Amidst the stars of flesh
An illusion both full and empty"""

poem = Poem(text=poem_text, filepath=Path("example.txt"))

# Analyze it
analysis = analyze_poem(poem)

# Access results
print(analysis['syllables_per_line'])  # [[5, 6, 9]]
print(analysis['line_counts'])          # [3]
print(analysis['poetic_devices'])       # [{'anaphora': [], 'rhymes': ['ABC', 'No recognized rhyme pattern']}]
```

### Example Output

For a poem like:
```
Born out of the void
Amidst the stars of flesh
An illusion both full and empty
O'er the abyss' watchful maw

Gazes into the weary eyes of a lost stalker
```

Oracle generates:
```
Stanza 1:
Born out of the void
Amidst the stars of flesh
An illusion both full and empty
O'er the abyss' watchful maw
Lines: 4
Syllables per line: [5, 6, 9, 7]

Rhymes: ['ABCD', 'No recognized rhyme pattern']

Stanza 2:
Gazes into the weary eyes of a lost stalker
Lines: 1
Syllables per line: [13]
```

## Web API

The web interface talks to three endpoints served by the same FastAPI app.

### Endpoints

#### `GET /`

Serves the main page: the poem submission form, wired with HTMX (`hx-post="/analyze"`).

#### `POST /analyze`

Analyzes a submitted poem and returns an HTML fragment that HTMX swaps into the result area.

**Request:** form data (not JSON):
- `poem_text` (required) — the poem text
- `title` (optional, defaults to "Untitled")

**Response:** an HTML fragment rendered from the `analysis.html` template — either the per-stanza analysis (stanza text, line counts, syllables per line, anaphora, rhyme scheme) or an error message. Errors are returned with HTTP 200 so HTMX swaps them into the page instead of ignoring the response.

#### `GET /health`

Health check for the API and its dependencies. Verifies the CMU dictionary loaded by counting syllables in "rhythm" (2 = CMU works, 1 = fallback only).

**Response:**
```json
{
  "status": "healthy",
  "syllable_counter": "operational",
  "cmu_dict": "loaded",
  "message": "CMU works correctly",
  "test_word": "rhythm",
  "test_word_syllables_count": 2
}
```

## Frontend

The web interface is server-rendered: FastAPI renders Jinja2 templates and HTMX swaps HTML fragments into the page. There is no separate JavaScript application and no build step.

### Features

- **Poem input form** with optional title and text fields
- **In-place results** — the `POST /analyze` fragment is swapped into the page by HTMX, no reload
- **Formatted output** displaying stanza text, line counts, syllables per line, anaphora, and rhyme scheme
- **Inline error messages** rendered in the result area
- **Self-contained styling** (inline CSS in the template); HTMX is served locally from `static/`, no CDN dependency

### Technology Stack

- HTMX (served from `static/htmx.min.js`)
- Jinja2 templates (`oracle/templates/`, server-rendered with autoescaping)

## Project Structure

```
oracle-of-the-abyss/
├── oracle/                      # Python backend
│   ├── api.py                   # FastAPI app: endpoints, template rendering, static serving
│   ├── analyzer.py              # Main analysis orchestration
│   ├── poem_model.py            # Poem dataclass with cached properties
│   ├── analysis/                # Poetic device detection
│   │   ├── base.py              # Anaphora detection
│   │   └── rhymes.py            # Rhyme scheme detection
│   ├── parser.py                # Text parsing into domain objects
│   ├── domain_objects.py        # Core domain models (Word, Line, Stanza)
│   ├── syllable_counter.py      # Syllable counting logic
│   ├── utils.py                 # Helper functions (title detection)
│   ├── main.py                  # CLI entry point
│   ├── templates/               # Jinja2 templates (index.html, analysis.html)
│   └── intern/
│       └── lookout.py           # Performance monitoring
├── static/
│   └── htmx.min.js              # HTMX library served at /static
├── tests/                       # Test suite
├── docs/                        # pdoc-generated API documentation
├── user poems/                  # Sample poem files
├── Dockerfile                   # Single-stage Docker build
├── render.yaml                  # Render deployment config
└── pyproject.toml               # Python project metadata
```

For a detailed overview of the application architecture and data flow, see [Architecture.md](Architecture.md).

## Development

### Running Tests

```bash
poetry run pytest
```

### Project Principles

This project emphasizes correctness, clarity, and incremental design.
Testing is used as a safety net and as executable documentation of expected behavior, rather than strict test-first development in all areas.

- Tests are added when behavior becomes clear and stable
- Exploratory implementation may precede tests for heuristic or algorithmic components
- Architecture favors modular design and explicit domain objects over quick fixes

## Technical Details

### Syllable Counting Algorithm

1. Check CMU dictionary for exact word match
2. Try lowercase version
3. Detect and handle elisions (vowel + apostrophe + vowel)
4. Strip punctuation and retry
5. Fall back to vowel-group counting

### Poetic Device Detection

The `analyze_poem` pipeline runs stanza-level heuristics from `oracle/analysis/`:

- **Anaphora** (`base.py`) — detects repeated opening phrases on consecutive lines
- **Rhyme schemes** (`rhymes.py`) — assigns scheme letters based on phonemes from the last stressed vowel onward, and names common patterns (Rhyming Couplets, Alternating Rhyme, Enclosed Rhyme, …)

Results are surfaced per stanza in the `poetic_devices` field of CLI and programmatic output.

### Handling Multiple Pronunciations

Words with multiple pronunciations in the CMU dictionary currently use the first (most common) variant. Future versions will explore all pronunciation combinations to identify consistent metrical patterns.

## Deployment

The application is deployed on [Render](https://oracle-of-the-abyss.onrender.com).

### Deployment Configuration

The `render.yaml` file configures automatic deployment:

```yaml
services:
  - type: web
    name: oracle-api
    runtime: docker
    envVars:
      - key: PORT
        value: 10000
```

The Dockerfile is a single-stage build:
1. Base `python:3.13-slim`; installs `requirements.txt`
2. Copies `oracle/` (templates included) and `static/`; starts Uvicorn (`oracle.api:app`) on the `PORT` env var (default 8000)

## Known Limitations

- **Whitespace handling:** Leading whitespace and indentation in poem files are stripped during parsing. This affects visual formatting in the analysis output but does not impact syllable counting.
- **Pronunciation variants:** The syllable counter currently uses the first pronunciation variant from the CMU dictionary, which may not always reflect the intended pronunciation in context. For example, "our" could be 2 syllables or 1 syllable.

I'm aware of these limitations and will address them as the project continues.

## Roadmap

- [ ] Support for multiple pronunciation variants per word
- [ ] Pattern detection across stanzas (rhyme schemes, meter)
- [x] CLI with arguments for custom folders and performance mode
- [x] Web interface (server-rendered HTMX frontend)
- [ ] CLI output format options (JSON / markdown / plain text)
- [ ] Improved error handling and user feedback
- [ ] Performance optimization for large poem collections

## License

MIT License - see LICENSE file for details

## Contributing

This is a personal learning project, but suggestions and feedback are welcome! Feel free to open an issue to discuss potential improvements.

## Acknowledgments

- CMU Pronouncing Dictionary for phonetic data  
- NLTK (Apache License 2.0) for dictionary access  

See `LICENSE` (MIT) for this project's license, `LICENSE-APACHE` for NLTK's license, and `LICENSE-CMU` for the CMU Pronouncing Dictionary's license.
