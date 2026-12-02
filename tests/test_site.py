"""Smoke tests: every page renders, data is complete, and privacy rules hold.

Run with: .venv/bin/python -m pytest -q
"""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import blog_service
from app.services.portfolio import PROJECT_FIELDS, PROJECTS

ROOT = Path(__file__).resolve().parents[1]
client = TestClient(app)

PAGES = [
    "/", "/about", "/experience", "/projects", "/blog", "/contact", "/now",
    "/projects?domain=Telecom", "/projects?tech=Apache%20Kafka", "/blog?q=kafka",
    *[f"/projects/{p.slug}" for p in PROJECTS],
    *[f"/blog/{p.slug}" for p in blog_service.list_posts()],
]

# Indian mobile numbers and generic +CC phone formats.
PHONE = re.compile(r"(\+91[\s-]?)?\b[6-9]\d{9}\b|\+\d{1,3}[\s-]?\d{3,5}[\s-]?\d{4,6}")


@pytest.mark.parametrize("path", PAGES)
def test_page_renders(path):
    res = client.get(path)
    assert res.status_code == 200, path
    html = res.text
    assert "<title>" in html and 'name="description"' in html
    assert 'property="og:title"' in html
    assert "<h1" in html, f"{path} has no h1"
    assert html.count("<h1") == 1, f"{path} has more than one h1"


@pytest.mark.parametrize("path", PAGES)
def test_no_phone_number_published(path):
    assert not PHONE.search(client.get(path).text), f"phone-like number on {path}"


def test_unique_titles_and_descriptions():
    seen_titles, seen_desc = set(), set()
    for path in PAGES:
        if "?" in path:
            continue
        html = client.get(path).text
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
        desc = re.search(r'name="description" content="(.*?)"', html).group(1)
        assert title not in seen_titles, f"duplicate title: {title}"
        assert desc not in seen_desc, f"duplicate description on {path}"
        seen_titles.add(title)
        seen_desc.add(desc)


@pytest.mark.parametrize("path", ["/", "/about"])
def test_person_schema(path):
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', client.get(path).text, re.S)
    types = [json.loads(b)["@type"] for b in blocks]
    assert "Person" in types


@pytest.mark.parametrize("project", PROJECTS, ids=lambda p: p.slug)
def test_project_page_schema_and_sections(project):
    html = client.get(f"/projects/{project.slug}").text
    blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    assert any(b["@type"] == "CreativeWork" and b["name"] == project.title for b in blocks)
    for section in ("Overview", "What I built", "Highlights", "Tech stack", "Related blog posts"):
        assert section in html


def test_project_data_complete():
    raw = json.loads((ROOT / "data" / "projects.json").read_text())
    for record in raw:
        assert set(PROJECT_FIELDS) <= record.keys(), record["slug"]
        assert record["highlights"] and record["tech"] and record["bullets"]


def test_featured_projects_on_home():
    html = client.get("/").text
    assert "RF Engineering Site Build Automation" in html
    assert "Retail Client Status Page" in html


def test_domain_filter():
    html = client.get("/projects?domain=Energy").text
    assert "Energy Sector Incident Automation" in html
    assert "Retail Client Status Page" not in html


def test_sitemap_lists_projects():
    xml = client.get("/sitemap.xml").text
    for p in PROJECTS:
        assert f"/projects/{p.slug}" in xml
    assert "/experience" in xml


def test_404_and_redirect():
    assert client.get("/projects/does-not-exist").status_code == 404
    res = client.get("/skills", follow_redirects=False)
    assert res.status_code == 301 and res.headers["location"] == "/experience#skills"


def test_healthz_and_headers():
    res = client.get("/healthz")
    assert res.status_code == 200 and res.json() == {"status": "ok"}
    assert res.headers["x-content-type-options"] == "nosniff"
    font = client.get("/static/fonts/space-grotesk-latin-700-normal.woff2")
    assert "immutable" in font.headers["cache-control"]


def test_api_docs_disabled():
    assert client.get("/docs").status_code == 404


def test_canonical_uses_production_domain():
    assert 'href="https://pratyush-chaturvedi.com/about"' in client.get("/about").text
