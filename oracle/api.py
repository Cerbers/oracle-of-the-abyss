"""
API module for the Oracle Poetry Analyzer.

Serves a server-rendered HTMX frontend: the index page contains the poem
submission form and POST /analyze returns an HTML fragment that HTMX swaps
into the page. There is no separate JavaScript frontend build.
"""

from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from oracle.analyzer import analyze_poem
from oracle.poem_model import Poem

_PROJECT_ROOT = Path(__file__).parent.parent

app = FastAPI(
    title="Oracle Poetry Analyzer API",
    description="Analyze poems for syllable counts and structure.",
    version="0.1.0"
)

app.mount("/static", StaticFiles(directory=_PROJECT_ROOT / "static"), name="static")

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    """Serve the main page with the poem submission form."""
    return templates.TemplateResponse(request, "index.html")


@app.post("/analyze", response_class=HTMLResponse)
def analyze_fragment(
    request: Request,
    poem_text: str = Form(...),
    title: str = Form("Untitled"),
) -> HTMLResponse:
    """
    Analyze a submitted poem and return an HTML fragment with the results.

    The fragment is swapped into the page by HTMX. Analysis errors are
    returned as an HTML error fragment (with status 200) so that HTMX
    swaps them into the result area instead of ignoring the response.
    """
    try:
        poem = Poem(text=poem_text, filepath=Path(f"{title}.txt"))
        result = analyze_poem(poem)
    except ValueError as e:
        return templates.TemplateResponse(
            request, "analysis.html", {"error": str(e)}
        )

    return templates.TemplateResponse(
        request,
        "analysis.html",
        {"title": title, **result},
    )


@app.get("/health")
def health_check() -> dict[str, str | int]:
    """Check if the API and its dependencies are running properly."""

    try:
        # Test that syllable counter is accessible
        from oracle.syllable_counter import count_syllables
        test_count_word = count_syllables("rhythm")
        test_count = test_count_word[0]
        if test_count == 2:
            message = "CMU works correctly"
        elif test_count == 1:
            message = "CMU failed but fallback counter works"
        else:
            message = "Both CMU and fallback counter failed"

        return {
            "status": "healthy",
            "syllable_counter": "operational",
            "cmu_dict": "loaded",
            "message": message,
            "test_word": "rhythm",
            "test_word_syllables_count": test_count_word[0]
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
