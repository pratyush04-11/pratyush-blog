"""File-based blog: Markdown posts with YAML frontmatter in content/posts/."""

from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path
import math
import re

import frontmatter
import markdown

POSTS_DIR = Path(__file__).resolve().parents[2] / "content" / "posts"
WORDS_PER_MINUTE = 220


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: date
    category: str
    summary: str
    html: str
    toc: str
    reading_time: int
    tags: tuple = field(default_factory=tuple)
    projects: tuple = field(default_factory=tuple)  # related project slugs

    @property
    def search_text(self) -> str:
        return " ".join([self.title, self.summary, self.category, *self.tags]).lower()


def _render(body: str) -> tuple[str, str]:
    md = markdown.Markdown(
        extensions=["fenced_code", "codehilite", "tables", "toc"],
        extension_configs={
            "codehilite": {"guess_lang": False, "css_class": "highlight"},
            "toc": {"permalink": False, "toc_depth": "2-3"},
        },
    )
    html = md.convert(body)
    return html, md.toc


def _load(path: Path) -> Post:
    doc = frontmatter.load(path)
    html, toc = _render(doc.content)
    words = len(re.findall(r"\w+", doc.content))
    published = doc.get("date")
    if isinstance(published, str):
        published = date.fromisoformat(published)
    return Post(
        slug=path.stem,
        title=doc.get("title", path.stem.replace("-", " ").title()),
        date=published or date.today(),
        category=doc.get("category", "General"),
        summary=doc.get("summary", ""),
        html=html,
        toc=toc,
        reading_time=max(1, math.ceil(words / WORDS_PER_MINUTE)),
        tags=tuple(doc.get("tags", [])),
        projects=tuple(doc.get("projects", [])),
    )


@lru_cache(maxsize=1)
def _all_posts() -> tuple[Post, ...]:
    posts = [
        _load(p)
        for p in POSTS_DIR.glob("*.md")
        if p.read_text(encoding="utf-8").strip()
    ]
    return tuple(sorted(posts, key=lambda p: p.date, reverse=True))


def list_posts(q: str | None = None, category: str | None = None) -> list[Post]:
    posts = list(_all_posts())
    if category:
        posts = [p for p in posts if p.category.lower() == category.lower()]
    if q:
        terms = q.lower().split()
        posts = [p for p in posts if all(t in p.search_text for t in terms)]
    return posts


def get_post(slug: str) -> Post | None:
    return next((p for p in _all_posts() if p.slug == slug), None)


def adjacent(slug: str) -> tuple[Post | None, Post | None]:
    """Return (newer, older) neighbours of a post."""
    posts = _all_posts()
    for i, p in enumerate(posts):
        if p.slug == slug:
            newer = posts[i - 1] if i > 0 else None
            older = posts[i + 1] if i + 1 < len(posts) else None
            return newer, older
    return None, None


def posts_for_project(slug: str) -> list[Post]:
    """Posts that list this project slug under `projects:` in their frontmatter."""
    return [p for p in _all_posts() if slug in p.projects]


def categories() -> list[str]:
    return sorted({p.category for p in _all_posts()})
