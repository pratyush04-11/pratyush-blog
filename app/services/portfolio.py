"""Typed access to portfolio content stored in data/*.json.

data/profile.json, data/experience.json and data/projects.json mirror
portfolio_content.md (the single source of truth). Data is validated at import
time, so a missing field fails fast at startup instead of rendering a broken page.
"""

from dataclasses import dataclass
from datetime import date
from functools import cached_property
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DIAGRAM_DIR = ROOT / "app" / "static" / "image-assets" / "projects"

# Display order for the domain filter on /projects.
DOMAIN_ORDER = ["Telecom", "Retail", "Energy", "Airline", "Internal tooling"]


def _load(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def _require(record: dict, fields: tuple[str, ...], source: str) -> None:
    missing = [f for f in fields if f not in record]
    if missing:
        raise ValueError(f"{source}: missing fields {missing} in {record.get('slug') or record.get('role')}")


def _month(value: str | None) -> date | None:
    """Parse "YYYY-MM" into a date (first of the month)."""
    if not value:
        return None
    year, month = value.split("-")
    return date(int(year), int(month), 1)


def _period(start: date | None, end: date | None) -> str:
    if not start:
        return "TODO: dates"
    return f"{start:%b %Y} – {end:%b %Y}" if end else f"{start:%b %Y} – Present"


@dataclass(frozen=True)
class Job:
    role: str
    company: str
    location: str
    start: date
    end: date | None
    summary: str
    bullets: tuple[str, ...]
    tech: tuple[str, ...]

    @property
    def period(self) -> str:
        return _period(self.start, self.end)

    @property
    def current(self) -> bool:
        return self.end is None


@dataclass(frozen=True)
class Project:
    slug: str
    title: str
    company: str
    role: str
    start: date | None
    end: date | None
    domain: str
    overview: str
    bullets: tuple[str, ...]
    highlights: tuple[str, ...]
    tech: tuple[str, ...]
    featured: bool

    @property
    def period(self) -> str:
        return _period(self.start, self.end)

    @property
    def diagram_path(self) -> str:
        return f"image-assets/projects/{self.slug}.svg"

    @cached_property
    def diagram_svg(self) -> str:
        """Inline SVG markup, so the diagram follows the light/dark theme."""
        path = DIAGRAM_DIR / f"{self.slug}.svg"
        return path.read_text(encoding="utf-8") if path.exists() else ""

    @property
    def search_tech(self) -> str:
        return "|".join(t.lower() for t in self.tech)


JOB_FIELDS = ("role", "company", "location", "start", "end", "summary", "bullets", "tech")
PROJECT_FIELDS = (
    "slug", "title", "company", "role", "start", "end", "domain",
    "overview", "bullets", "highlights", "tech", "featured",
)


def _build_jobs() -> tuple[Job, ...]:
    jobs = []
    for raw in _load("experience.json"):
        _require(raw, JOB_FIELDS, "experience.json")
        jobs.append(Job(
            role=raw["role"], company=raw["company"], location=raw["location"],
            start=_month(raw["start"]), end=_month(raw["end"]), summary=raw["summary"],
            bullets=tuple(raw["bullets"]), tech=tuple(raw["tech"]),
        ))
    # Newest first; current role always on top.
    return tuple(sorted(jobs, key=lambda j: (j.end or date.max, j.start), reverse=True))


def _build_projects() -> tuple[Project, ...]:
    projects = []
    for raw in _load("projects.json"):
        _require(raw, PROJECT_FIELDS, "projects.json")
        projects.append(Project(
            slug=raw["slug"], title=raw["title"], company=raw["company"], role=raw["role"],
            start=_month(raw["start"]), end=_month(raw["end"]), domain=raw["domain"],
            overview=raw["overview"], bullets=tuple(raw["bullets"]),
            highlights=tuple(raw["highlights"]), tech=tuple(raw["tech"]),
            featured=bool(raw["featured"]),
        ))
    slugs = [p.slug for p in projects]
    if len(slugs) != len(set(slugs)):
        raise ValueError("projects.json: duplicate slugs")
    return tuple(projects)  # keep file order (curated)


PROFILE: dict = _load("profile.json")
SITE_URL: str = PROFILE["site_url"].rstrip("/")
SKILLS: list[dict] = PROFILE["skills"]
EXPERIENCE: tuple[Job, ...] = _build_jobs()
PROJECTS: tuple[Project, ...] = _build_projects()

DOMAINS: list[str] = [d for d in DOMAIN_ORDER if any(p.domain == d for p in PROJECTS)] + sorted(
    {p.domain for p in PROJECTS} - set(DOMAIN_ORDER)
)
TECH: list[str] = sorted({t for p in PROJECTS for t in p.tech}, key=str.lower)

STATS = [
    (PROFILE["years"], "Years"),
    (f"{len(PROJECTS):02d}", "Projects"),
    (f"{len({j.company for j in EXPERIENCE}):02d}", "Companies"),
    (f"{len(next(g['items'] for g in SKILLS if g['category'] == 'Domains')):02d}", "Domains"),
]


def featured_projects() -> list[Project]:
    return [p for p in PROJECTS if p.featured]


def get_project(slug: str) -> Project | None:
    return next((p for p in PROJECTS if p.slug == slug), None)


def filter_projects(domain: str | None = None, tech: str | None = None) -> list[Project]:
    result = list(PROJECTS)
    if domain:
        result = [p for p in result if p.domain.lower() == domain.lower()]
    if tech:
        result = [p for p in result if tech.lower() in (t.lower() for t in p.tech)]
    return result


def adjacent_projects(slug: str) -> tuple[Project | None, Project | None]:
    for i, p in enumerate(PROJECTS):
        if p.slug == slug:
            prev = PROJECTS[i - 1] if i > 0 else None
            nxt = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else None
            return prev, nxt
    return None, None


def is_todo(value) -> bool:
    return isinstance(value, str) and "TODO" in value
