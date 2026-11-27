import pytest
from fastapi.testclient import TestClient
from oracle.api import app


client = TestClient(app)


class TestIndexEndpoint:
    """Tests for the / endpoint serving the HTMX page."""

    def test_index_returns_200_html(self):
        """Test that the index page is served as HTML."""
        response = client.get("/")

        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_index_contains_poem_form(self):
        """Test that the index page contains the poem submission form."""
        response = client.get("/")

        assert 'name="poem_text"' in response.text
        assert 'name="title"' in response.text
        assert 'hx-post="/analyze"' in response.text

    def test_index_loads_htmx(self):
        """Test that the index page loads the HTMX script."""
        response = client.get("/")

        assert "/static/htmx.min.js" in response.text

    def test_htmx_script_is_served(self):
        """Test that the HTMX script is served from the static mount."""
        response = client.get("/static/htmx.min.js")

        assert response.status_code == 200


class TestAnalyzeEndpoint:
    """Tests for the /analyze endpoint returning HTML fragments."""

    def test_analyze_single_poem_valid_request(self):
        """Test analyzing a single poem with valid form data."""
        response = client.post("/analyze", data={
            "poem_text": "Born out of the void\nAmidst the stars of flesh\nAn illusion both full and empty",
            "title": "Test Poem"
        })

        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        assert "Test Poem" in response.text
        assert "Born out of the void" in response.text
        assert "Lines: 3" in response.text
        assert "Syllables per line:" in response.text

    def test_analyze_poem_with_default_title(self):
        """Test that poem analysis works with default title when not provided."""
        response = client.post("/analyze", data={
            "poem_text": "Roses are red\nViolets are blue"
        })

        assert response.status_code == 200
        assert "Untitled" in response.text

    def test_analyze_poem_with_multiple_stanzas(self):
        """Test analyzing a poem with multiple stanzas."""
        response = client.post("/analyze", data={
            "poem_text": "First stanza line one\nFirst stanza line two\n\nSecond stanza line one\nSecond stanza line two",
            "title": "Multi-Stanza"
        })

        assert response.status_code == 200
        assert "Stanza 1" in response.text
        assert "Stanza 2" in response.text

    def test_analyze_poem_whitespace_only_text_returns_error_fragment(self):
        """Test that whitespace-only poem text returns an HTML error fragment."""
        response = client.post("/analyze", data={
            "poem_text": "   \n  \n",
            "title": "Empty"
        })

        assert response.status_code == 200
        assert "Error" in response.text
        assert "cannot be empty" in response.text

    def test_analyze_poem_empty_text_returns_422(self):
        """Test that an empty poem_text form field is rejected as missing (422)."""
        response = client.post("/analyze", data={
            "poem_text": "",
            "title": "Empty"
        })

        assert response.status_code == 422

    def test_analyze_poem_missing_poem_text_returns_422(self):
        """Test that missing required poem_text field returns 422 Unprocessable Entity."""
        response = client.post("/analyze", data={
            "title": "No Text"
        })

        assert response.status_code == 422

    def test_analyze_poem_shows_rhyme_scheme(self):
        """Test that rhyme scheme detection appears in the analysis fragment."""
        response = client.post("/analyze", data={
            "poem_text": "The cat sat on the mat\nThe dog ran past the log",
            "title": "Rhymes"
        })

        assert response.status_code == 200
        assert "Rhyme scheme:" in response.text

    def test_analyze_poem_escapes_html(self):
        """Test that poem text is HTML-escaped in the response."""
        response = client.post("/analyze", data={
            "poem_text": "<script>alert('x')</script>\nanother line",
            "title": "Escape"
        })

        assert response.status_code == 200
        assert "<script>alert" not in response.text


class TestHealthCheckEndpoint:
    """Tests for the /health endpoint."""

    def test_health_check_returns_200(self):
        """Test that health check endpoint returns 200 OK."""
        response = client.get("/health")

        assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    def test_health_check_returns_status_field(self):
        """Test that health check returns a status field."""
        response = client.get("/health")

        data = response.json()
        assert "status" in data, f"Response missing 'status' field. Got: {data}"
        assert data["status"] in ["healthy", "unhealthy"], f"Invalid status value: {data['status']}"

    def test_health_check_returns_syllable_counter_status(self):
        """Test that health check includes syllable counter status."""
        response = client.get("/health")

        data = response.json()
        if data["status"] == "healthy":
            assert "syllable_counter" in data, f"Healthy response missing 'syllable_counter' field. Got: {data}"
            assert data["syllable_counter"] == "operational", f"Expected syllable_counter 'operational', got: {data['syllable_counter']}"
            assert "cmu_dict" in data, f"Healthy response missing 'cmu_dict' field. Got: {data}"
            assert data["cmu_dict"] == "loaded", f"Expected cmu_dict 'loaded', got: {data['cmu_dict']}"

    def test_health_check_returns_message(self):
        """Test that health check includes message."""
        response = client.get("/health")

        data = response.json()
        if data["status"] == "healthy":
            assert "message" in data, f"Healthy response missing 'message' field. Got: {data}"
            assert data["message"] in ["CMU works correctly", "CMU failed but fallback counter works", "Both CMU and fallback counter failed"], f"Invalid message value: {data['message']}"


class TestAPIIntegration:
    """Integration tests for the API."""

    def test_real_poem_analysis(self):
        """Test analyzing a real poem with known structure."""
        poem_text = """"Voidborn"
Born out of the void
Amidst the stars of flesh
An illusion both full and empty
O'er the abyss' watchful maw

Gazes into the weary eyes of a lost stalker
Who lies in blood-flow of the night"""

        response = client.post("/analyze", data={
            "poem_text": poem_text,
            "title": "Voidborn"
        })

        assert response.status_code == 200
        assert "Voidborn" in response.text
        assert "Stanza 1" in response.text
        assert "Stanza 2" in response.text
        assert "Lines: 4" in response.text
        assert "Lines: 2" in response.text
